import { useFaceSearch } from "./hooks/useFaceSearch";

const BACKEND_URL = import.meta.env.VITE_BACKEND_URL;

const App = () => {
  const {
    selectedFile,
    result,
    error,
    loading,
    handleFileChange,
    handleSubmit,
    reset,
  } = useFaceSearch();

  return (
    <div className={`bg-slate-100 mx-auto my-12 p-8 max-w-4xl`}>
      <h1 className="text-3xl font-bold mb-2">Sosia</h1>

      {error && <div className=" text-red-700 mt-2 mb-2">Error: {error}</div>}

      {/* Home page */}
      {!result && (
        <div className="grid grid-cols-2 gap-8">
          <div>
            <p className="text-gray-700 mb-4">
              Find your historical doppelganger via a classical painting by
              uploading a photo:
            </p>

            <form onSubmit={handleSubmit}>
              <div className="mb-4">
                <input
                  type="file"
                  accept="image/*"
                  onChange={handleFileChange}
                  className="block w-full text-sm text-gray-500 file:mr-4 file:py-2 file:px-4 file:text-sm file:font-semibold file:bg-emerald-500 hover:file:bg-emerald-400 file:text-white cursor-pointer"
                />
              </div>

              <div className="mb-6">
                <p className="font-semibold mb-2">For best results:</p>
                <ul className="text-gray-700 list-disc list-inside space-y-1">
                  <li>ensure your full face is visible</li>
                  <li>do not wear glasses</li>
                  <li>try not to smile</li>
                </ul>
              </div>

              <button
                type="submit"
                disabled={loading || !selectedFile}
                className="w-full py-2 px-4 bg-emerald-500 hover:bg-emerald-400 text-white font-semibold hover:cursor-pointer disabled:bg-gray-400 disabled:cursor-not-allowed"
              >
                {loading ? "Searching..." : "Search"}
              </button>
            </form>
          </div>

          <div className="flex items-center justify-center">
            {selectedFile ? (
              <img
                src={URL.createObjectURL(selectedFile)}
                alt="Uploaded preview"
                className="max-w-sm h-auto"
              />
            ) : (
              <div className="text-gray-400 text-center">
                <p>Your image preview will appear here</p>
              </div>
            )}
          </div>
        </div>
      )}

      {/* Search page */}
      {result && (
        <div>
          <div className="grid grid-cols-2 gap-8 mb-6">
            <div>
              <h2 className="text-xl mb-2 text-center">You</h2>
              <img
                src={URL.createObjectURL(selectedFile!)}
                alt="Uploaded"
                className="max-w-sm h-auto"
              />
            </div>

            <div>
              <h2 className="text-xl mb-2 text-center">Your Doppelganger</h2>
              <img
                src={`${BACKEND_URL}/paintings/${result.image_file}`}
                alt="Matched painting"
                className="max-w-sm h-auto"
              />
            </div>
          </div>

          <div className="flex justify-center">
            <button
              onClick={reset}
              className="py-2 px-4 bg-emerald-500 hover:bg-emerald-400 text-white font-semibold hover:cursor-pointer"
            >
              Upload Another
            </button>
          </div>
        </div>
      )}
    </div>
  );
};

export default App;
