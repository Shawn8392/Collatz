import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_126_13 : CheckCore.checkPart 126 16 13 = true := by native_decide
