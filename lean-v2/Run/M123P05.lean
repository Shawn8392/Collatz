import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_123_5 : CheckCore.checkPart 123 8 5 = true := by native_decide
