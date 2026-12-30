import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_121_3 : CheckCore.checkPart 121 4 3 = true := by native_decide
