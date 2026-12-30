import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_126_5 : CheckCore.checkPart 126 16 5 = true := by native_decide
