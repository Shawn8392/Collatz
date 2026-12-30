import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_121_1 : CheckCore.checkPart 121 4 1 = true := by native_decide
