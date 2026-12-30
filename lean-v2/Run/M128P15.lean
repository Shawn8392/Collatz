import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_128_15 : CheckCore.checkPart 128 16 15 = true := by native_decide
