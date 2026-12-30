import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_104_0 : CheckCore.checkPart 104 1 0 = true := by native_decide
