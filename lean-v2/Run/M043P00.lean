import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_43_0 : CheckCore.checkPart 43 1 0 = true := by native_decide
