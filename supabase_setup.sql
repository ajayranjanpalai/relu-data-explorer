-- Optional Supabase SQL setup for Relu Consultancy Bonus Challenge

create table if not exists public.disney_cruises (
  id bigserial primary key,
  "Page" integer,
  "Product ID" text,
  "Title" text,
  "Destination" text,
  "Theme / Holiday" text,
  "Duration" text,
  "Ship" text,
  "Departing From" text,
  "Ending Port" text,
  "Ports of Call" text,
  "Available Dates Count" integer,
  "Date Range" text,
  "Sail Dates" text,
  "Price From (USD)" text,
  "Price From (INR)" text,
  "Booking URL" text
);

create table if not exists public.ingredients_suppliers (
  id bigserial primary key,
  "Company Name" text,
  "Company Description" text,
  "Sales Markets" text,
  "Primary Business Activity" text,
  "Categories" text,
  "Events" text,
  "Address" text,
  "Email" text,
  "Telephone" text,
  "Website" text
);
