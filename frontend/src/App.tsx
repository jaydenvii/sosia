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
  } = useFaceSearch();

  return (
    <div>
      <h1>Sosia</h1>
      <form onSubmit={handleSubmit}>
        <input type="file" accept="image/*" onChange={handleFileChange} />
        <button type="submit" disabled={loading}>
          {loading ? "Searching..." : "Search"}
        </button>
      </form>

      {error && <p>Error: {error}</p>}

      {selectedFile && (
        <div>
          <h2>your image</h2>
          <img src={URL.createObjectURL(selectedFile)} />
        </div>
      )}

      {result && (
        <div>
          <h2>match found!</h2>
          <img
            src={`${BACKEND_URL}/paintings/${result.image_file}`}
            alt="Matched painting"
          />
        </div>
      )}
    </div>
  );
};

export default App;
