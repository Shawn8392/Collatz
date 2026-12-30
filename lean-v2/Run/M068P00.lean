import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_68_0 : CheckCore.checkPart 68 1 0 = true := by native_decide
