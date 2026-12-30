import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_126_14 : CheckCore.checkPart 126 16 14 = true := by native_decide
