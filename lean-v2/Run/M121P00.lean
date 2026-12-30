import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_121_0 : CheckCore.checkPart 121 4 0 = true := by native_decide
