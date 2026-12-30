import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_66_0 : CheckCore.checkPart 66 1 0 = true := by native_decide
