import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_86_0 : CheckCore.checkPart 86 1 0 = true := by native_decide
