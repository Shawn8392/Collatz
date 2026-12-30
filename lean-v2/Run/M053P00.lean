import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_53_0 : CheckCore.checkPart 53 1 0 = true := by native_decide
