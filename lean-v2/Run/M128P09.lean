import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_128_9 : CheckCore.checkPart 128 16 9 = true := by native_decide
