import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_123_4 : CheckCore.checkPart 123 8 4 = true := by native_decide
