import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_128_11 : CheckCore.checkPart 128 16 11 = true := by native_decide
