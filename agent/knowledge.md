# P04 engineering notes

Treat the task file as authoritative for signatures, semantics, placement, layout,
and tolerances. Use dataset documentation and the current reference to resolve
details. Reproduce all required entry points, including any variant functions.

- Check correctness first with an implementation that is easy to reason about.
  Use inference mode, FP32 arithmetic where required, and the specified output
  dtype. Move inputs to the parameter device and return ready CPU results. Bind
  shapes to actual inputs and parameters. Verify layout, padding, activation
  order, reduction axes, epsilon, and affine broadcasting. For an FP32 contract,
  widen before arithmetic even when both inputs are BF16, and restore the task's
  required output precision only after the computation.
- For inputs that arrive on CPU and parameters already on the device, capture the
  input dtype separately, find the parameter device, and pass both device and
  dtype to the input conversion. A dtype-only cast leaves the input on CPU.
- Each invocation may change inputs or parameters. Avoid caching tensor values
  across calls. For difficult cases verify odd shapes, non-contiguous inputs if
  supported, changing parameters, and several consecutive calls.
- Prefer large contiguous copies, fewer launches, and one conversion per operand.
  Use chunking if FP32 temporaries would exceed workspace limits. Reuse scratch
  only when synchronization, memory limits, and concurrent calls permit it.
- Consider Torch tensor cores only when task precision permits them. Triton can
  fuse pointwise epilogues and per-row normalization. Simpler Torch operations are
  useful fallbacks for shape tails and cases where launch overhead wins.
- Compare on identical fresh inputs, parameter placement, and pageable/pinned
  conditions. Include host-to-device, computation, device-to-host, and completion
  in timing. Look at correctness and call-to-call state before trading speed for
  memory or precision. Keep any startup compilation bounded.
