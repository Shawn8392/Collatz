import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_128_4 : CheckCore.checkPart 128 16 4 = true := by native_decide
