import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_97_0 : CheckCore.checkPart 97 1 0 = true := by native_decide
