import { NextResponse } from "next/server";
import { connectToDatabase } from "../../../lib/mongodb";

export async function GET(request) {
  try {
    const { db } = await connectToDatabase();
    const books = await db.collection("books").find({}).limit(20).toArray();
    return NextResponse.json({ books });
  } catch (error) {
    console.error("API Error:", error);
    return NextResponse.json(
      { message: "Failed to fetch books", error: error.message },
      { status: 500 }
    );
  }
}
