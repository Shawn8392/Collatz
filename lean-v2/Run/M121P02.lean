import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_121_2 : CheckCore.checkPart 121 4 2 = true := by native_decide
