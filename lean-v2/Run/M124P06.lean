import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_124_6 : CheckCore.checkPart 124 8 6 = true := by native_decide
