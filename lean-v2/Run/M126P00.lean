import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_126_0 : CheckCore.checkPart 126 16 0 = true := by native_decide
