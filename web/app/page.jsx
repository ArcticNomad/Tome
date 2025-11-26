export default function LandingPage() {
  return (
    <div className="flex flex-col items-center justify-center min-h-screen bg-gray-50">
      <main className="text-center p-8">
        <h1 className="text-5xl font-bold mb-4">Welcome to Tome</h1>
        <p className="text-xl text-gray-600 mb-8">
          Your AI-powered semantic e-book library.
        </p>
        <a
          href="/books"
          className="bg-blue-600 text-white font-semibold py-3 px-6 rounded-lg shadow-lg hover:bg-blue-700 transition-colors"
        >
          Explore the Library
        </a>
      </main>
    </div>
  );
}