import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_128_7 : CheckCore.checkPart 128 16 7 = true := by native_decide
