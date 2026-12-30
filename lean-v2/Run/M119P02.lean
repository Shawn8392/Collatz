import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_119_2 : CheckCore.checkPart 119 4 2 = true := by native_decide
