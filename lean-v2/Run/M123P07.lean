import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_123_7 : CheckCore.checkPart 123 8 7 = true := by native_decide
