import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_126_3 : CheckCore.checkPart 126 16 3 = true := by native_decide
