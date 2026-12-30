import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_119_0 : CheckCore.checkPart 119 4 0 = true := by native_decide
