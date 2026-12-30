import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_128_14 : CheckCore.checkPart 128 16 14 = true := by native_decide
