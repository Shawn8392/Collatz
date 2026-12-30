import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_126_11 : CheckCore.checkPart 126 16 11 = true := by native_decide
