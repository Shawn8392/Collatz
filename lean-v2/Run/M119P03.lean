import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_119_3 : CheckCore.checkPart 119 4 3 = true := by native_decide
