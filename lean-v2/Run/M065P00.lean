import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_65_0 : CheckCore.checkPart 65 1 0 = true := by native_decide
