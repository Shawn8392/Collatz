import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_128_13 : CheckCore.checkPart 128 16 13 = true := by native_decide
