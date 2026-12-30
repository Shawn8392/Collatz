import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_126_6 : CheckCore.checkPart 126 16 6 = true := by native_decide
