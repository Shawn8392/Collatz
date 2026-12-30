import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_128_2 : CheckCore.checkPart 128 16 2 = true := by native_decide
