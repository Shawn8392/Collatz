import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_126_8 : CheckCore.checkPart 126 16 8 = true := by native_decide
