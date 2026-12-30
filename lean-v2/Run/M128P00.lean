import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_128_0 : CheckCore.checkPart 128 16 0 = true := by native_decide
