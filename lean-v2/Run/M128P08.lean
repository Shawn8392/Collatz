import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_128_8 : CheckCore.checkPart 128 16 8 = true := by native_decide
