import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_128_3 : CheckCore.checkPart 128 16 3 = true := by native_decide
