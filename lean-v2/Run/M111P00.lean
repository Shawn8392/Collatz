import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_111_0 : CheckCore.checkPart 111 1 0 = true := by native_decide
