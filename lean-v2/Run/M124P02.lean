import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_124_2 : CheckCore.checkPart 124 8 2 = true := by native_decide
