domain insurance;
scope { local(in requestContext, out responseContext) { runRating; } }
application sppApp { environment testing { deploy insurance; } }
