import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_124_5 : CheckCore.checkPart 124 8 5 = true := by native_decide
