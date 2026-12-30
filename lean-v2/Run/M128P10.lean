import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_128_10 : CheckCore.checkPart 128 16 10 = true := by native_decide
