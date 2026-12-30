import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_119_1 : CheckCore.checkPart 119 4 1 = true := by native_decide
