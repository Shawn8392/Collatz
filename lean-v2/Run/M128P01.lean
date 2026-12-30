import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_128_1 : CheckCore.checkPart 128 16 1 = true := by native_decide
