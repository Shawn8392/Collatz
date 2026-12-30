import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_91_0 : CheckCore.checkPart 91 1 0 = true := by native_decide
