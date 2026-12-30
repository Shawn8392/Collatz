import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_124_4 : CheckCore.checkPart 124 8 4 = true := by native_decide
