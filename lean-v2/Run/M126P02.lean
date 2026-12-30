import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_126_2 : CheckCore.checkPart 126 16 2 = true := by native_decide
