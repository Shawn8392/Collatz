import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_126_10 : CheckCore.checkPart 126 16 10 = true := by native_decide
