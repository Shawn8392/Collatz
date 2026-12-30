import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_124_7 : CheckCore.checkPart 124 8 7 = true := by native_decide
