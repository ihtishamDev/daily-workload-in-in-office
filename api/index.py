import sys
import traceback

try:
	from app.main import app
except Exception as e:
	# Print traceback so Vercel logs capture the import error
	traceback.print_exc()
	# Create a minimal fallback app so the function doesn't crash silently
	from fastapi import FastAPI

	app = FastAPI()

	@app.get("/")
	def import_error():
		return {"status": "error", "detail": str(e)}

	# Ensure the error is visible in server logs
	sys.stderr.write("[startup-error] Failed importing app.main: %s\n" % (e,))