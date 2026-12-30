import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_123_2 : CheckCore.checkPart 123 8 2 = true := by native_decide
