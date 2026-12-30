import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_126_15 : CheckCore.checkPart 126 16 15 = true := by native_decide
