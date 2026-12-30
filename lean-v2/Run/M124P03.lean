import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_124_3 : CheckCore.checkPart 124 8 3 = true := by native_decide
