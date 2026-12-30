import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_128_6 : CheckCore.checkPart 128 16 6 = true := by native_decide
