import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_74_0 : CheckCore.checkPart 74 1 0 = true := by native_decide
