# P04 performance recipes

Use the current task and reference to choose which recipes apply. Keep the accepted
candidate's calling convention and variant entry points. Retain a general fallback
for layouts, dtypes, and operations to which a recipe does not apply.

- The complete timed path starts at fresh pageable CPU input and ends at a ready
  pageable CPU output. Compare direct transfer against fresh pinned input and
  output staging. For pinned staging, copy pageable input into a pinned tensor,
  enqueue H2D and compute, enqueue a copy into a pinned result, synchronize that
  stream, and copy the result into a new pageable CPU tensor. Include every step.
  Small convolution transfers often favor the direct path. Avoid a loop over
  batches or tiny tiles when a single transfer and launch is enough.
- Check the worst-case allocation before moving an entire tensor to the device.
  A full dense path can keep simultaneous BF16 input, FP32 converted input,
  accumulators, activations, and output live. Preserve a one-launch fast path
  for modest sizes. At large sizes, allocate the final pageable CPU tensor once
  and stream contiguous row blocks into it. Compute a block limit from both
  input and output row widths and all simultaneously live temporaries. Aim for
  below 192 MiB of peak staging and intermediates to leave headroom for library
  workspace. Buffer at most one or two chunks at a time; keep the actual
  on-device weights where they are and handle the final partial chunk.
- Matrix products with BF16 inputs and weights can use BF16 tensor-core operands
  and an FP32 accumulator. Read the actual K-by-N layout. A Triton tile can
  accumulate the product, add the affine bias in FP32, apply exact erf GELU,
  and write BF16 in one kernel. Use independent masks on the row, reduction,
  and output-width axes. Compare moderate row/output tiles rather than a
  large resource-heavy tile. A CUDA Torch matmul with FP32 output is a useful
  alternative when the library and operand dtype support it. Retain the FP32
  product through bias and activation before the final BF16 rounding.
- For convolution followed by ReLU, try one whole-batch BF16 cuDNN convolution,
  followed by in-place ReLU and one output transfer. Keep the supplied NCHW input
  and OIHW filters, stride and padding. Compare ordinary NCHW with a compatible
  channels-last compute layout including all layout conversion time. Use the
  original FP32 implementation for unsupported cases or precision failures.
- For small single-image 1x1 convolution, NCHW permits a channel-by-spatial
  matrix view, so an output-channel-by-input-channel matrix multiplies it
  without copying patches. For small 3x3 convolution, a tensor-core tile can
  gather a padded patch directly from NCHW using pixel/stride masks, multiply
  its BF16 values by BF16 weights, accumulate in FP32, then fuse bias and
  ReLU before writing NCHW BF16. Compare the full CPU-to-CPU path and retain
  cuDNN where it is faster. No shape table or memoized input is needed.
- A row-wise Triton kernel is useful for LayerNorm followed by pointwise gating.
  Accumulate the mean and centered variance in FP32. Run affine scale and bias,
  SiLU, and multiplication by the original input in FP32 in that same kernel, then
  store BF16. Mask odd row counts and widths. Count the actual width in both
  reductions. Tune the number of rows per block. Preserve the reference epsilon
  and read every call's live affine parameters.
- Test transfer choices separately from device arithmetic. For small tensors a
  direct CPU-to-device-to-CPU call can avoid both extra host copies. For a medium
  result compare a blocking pageable return with a pinned result followed by a
  host copy. For larger rows preserve bounded chunks. Select using the public
  measurements and small, independently sized matrix, convolution, and norm
  cases. Repeat after combining choices because allocator and stream state may
  change.
- Compare fresh buffers and changing input/parameters. Never cache outputs,
  computed tensors, or converted weights for reuse across distinct calls. Use
  explicit synchronization at the host-output boundary. Preserve the workspace
  and pinned-buffer limits from the task. Count all pinned scratch retained
  from earlier calls as well as current allocations. Avoid a permanent
  per-shape pool with no byte limit. A bounded scratch pool or short-lived
  buffers backed by the PyTorch allocator are sufficient. Prefer fresh pinned
  scratch per call. If keeping a pool, use at most 192 MiB of scratch to leave
  allocator and in-flight headroom. Release old buffers before allocating new
  ones and test the peak after many different matrix, conv, and norm shapes.
