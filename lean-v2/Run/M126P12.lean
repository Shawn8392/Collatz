import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_126_12 : CheckCore.checkPart 126 16 12 = true := by native_decide
