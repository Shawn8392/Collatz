import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_128_5 : CheckCore.checkPart 128 16 5 = true := by native_decide
