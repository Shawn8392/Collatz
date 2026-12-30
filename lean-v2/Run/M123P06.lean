import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_123_6 : CheckCore.checkPart 123 8 6 = true := by native_decide
