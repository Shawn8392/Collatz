import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_128_12 : CheckCore.checkPart 128 16 12 = true := by native_decide
