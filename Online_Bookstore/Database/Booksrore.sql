-- phpMyAdmin SQL Dump
-- version 5.2.1
-- https://www.phpmyadmin.net/
--
-- Host: 127.0.0.1
-- Generation Time: Dec 22, 2026 at 03:50 AM
-- Server version: 10.4.32-MariaDB
-- PHP Version: 8.2.12

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Database: `bookstore`
--
CREATE DATABASE IF NOT EXISTS `bookstore` DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci;
USE `bookstore`;

-- --------------------------------------------------------

--
-- Table structure for table `author`
--

CREATE TABLE `author` (
  `AuthorID` int(11) NOT NULL,
  `FName` varchar(50) DEFAULT NULL,
  `LName` varchar(50) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `author`
--

INSERT INTO `author` (`AuthorID`, `FName`, `LName`) VALUES
(1, 'John', 'Smith'),
(2, 'Robert', 'Brown'),
(3, 'Emily', 'Davis'),
(4, 'Michael', 'Wilson'),
(5, 'Sarah', 'Miller'),
(6, 'David', 'Taylor');

-- --------------------------------------------------------

--
-- Table structure for table `book`
--

CREATE TABLE `book` (
  `ISBN` varchar(20) NOT NULL,
  `Title` varchar(150) DEFAULT NULL,
  `Category` varchar(50) DEFAULT NULL,
  `Price` decimal(10,2) DEFAULT NULL CHECK (`Price` >= 0),
  `PublicationYear` int(11) DEFAULT NULL,
  `Stock` int(11) DEFAULT NULL CHECK (`Stock` >= 0),
  `StockThreshold` int(11) DEFAULT 5 CHECK (`StockThreshold` >= 0),
  `PublisherID` int(11) DEFAULT NULL
) ;

--
-- Dumping data for table `book`
--

INSERT INTO `book` (`ISBN`, `Title`, `Category`, `Price`, `PublicationYear`, `Stock`, `StockThreshold`, `PublisherID`) VALUES
('978001', 'Introduction to Physics', 'Science', 250.00, 2022, 20, 5, 1),
('978002', 'Modern Chemistry', 'Science', 300.00, 2021, 15, 5, 1),
('978003', 'History of Egypt', 'History', 180.00, 2019, 10, 3, 2),
('978004', 'World Geography', 'Geography', 220.00, 2020, 8, 4, 2),
('978005', 'Islamic Studies', 'Religion', 150.00, 2023, 25, 5, 3),
('978006', 'Introduction to Painting', 'Art', 200.00, 2022, 12, 3, 3),
('978007', 'Advanced Biology', 'Science', 350.00, 2024, 18, 5, 4),
('978008', 'Ancient Civilizations', 'History', 275.00, 2021, 6, 3, 4);

--
-- Triggers `book`
--
DELIMITER $$
CREATE TRIGGER `autoPublisherOrder` AFTER UPDATE ON `book` FOR EACH ROW BEGIN
    DECLARE newOrderID INT;
    DECLARE orderQuantity INT DEFAULT 10;
    IF OLD.Stock > OLD.StockThreshold
       AND NEW.Stock < NEW.StockThreshold THEN
        INSERT INTO PublisherOrder
        (OrderDate, Price, PublisherID, Status)
        VALUES
        (CURDATE(), NEW.Price * orderQuantity,
         NEW.PublisherID, 'Pending');
        SET newOrderID = LAST_INSERT_ID();
        INSERT INTO OrderItem
        (OrderID, ISBN, Quantity)
        VALUES
        (newOrderID, NEW.ISBN, orderQuantity);
    END IF;
END
$$
DELIMITER ;
DELIMITER $$
CREATE TRIGGER `preventNegativeStock` BEFORE UPDATE ON `book` FOR EACH ROW BEGIN
IF NEW.Stock < 0 THEN 
SIGNAL SQLSTATE '45000'
SET MESSAGE_TEXT ='Stock must be nonnegative ';
END IF ;
END
$$
DELIMITER ;

-- --------------------------------------------------------

--
-- Table structure for table `cartitem`
--

CREATE TABLE `cartitem` (
  `CartID` int(11) NOT NULL,
  `ISBN` varchar(20) NOT NULL,
  `Quantity` int(11) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `cartitem`
--

INSERT INTO `cartitem` (`CartID`, `ISBN`, `Quantity`) VALUES
(1, '978001', 1),
(1, '978002', 2),
(2, '978003', 1),
(2, '978004', 1),
(3, '978005', 2),
(4, '978006', 1),
(4, '978007', 1),
(5, '978008', 1);

-- --------------------------------------------------------

--
-- Table structure for table `creditcard`
--

CREATE TABLE `creditcard` (
  `CardNumber` varchar(30) NOT NULL,
  `ExpiryDate` date DEFAULT NULL,
  `CustomerID` int(11) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `creditcard`
--

INSERT INTO `creditcard` (`CardNumber`, `ExpiryDate`, `CustomerID`) VALUES
('TEST-CARD-001', '2028-05-01', 1),
('TEST-CARD-002', '2028-08-01', 2),
('TEST-CARD-003', '2029-01-01', 3),
('TEST-CARD-004', '2028-11-01', 4),
('TEST-CARD-005', '2029-03-01', 5);

-- --------------------------------------------------------

--
-- Table structure for table `customer`
--

CREATE TABLE `customer` (
  `UserID` int(11) NOT NULL,
  `ShippingAddress` varchar(255) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `customer`
--

INSERT INTO `customer` (`UserID`, `ShippingAddress`) VALUES
(1, 'Alexandria, Egypt'),
(2, 'Cairo, Egypt'),
(3, 'Giza, Egypt'),
(4, 'Mansoura, Egypt'),
(5, 'Tanta, Egypt');

-- --------------------------------------------------------

--
-- Table structure for table `customerorder`
--

CREATE TABLE `customerorder` (
  `OrderID` int(11) NOT NULL,
  `OrderDate` date NOT NULL,
  `Price` decimal(10,2) NOT NULL,
  `CustomerID` int(11) NOT NULL,
  `CardNumber` varchar(30) NOT NULL,
  `Status` varchar(20) NOT NULL
) ;

--
-- Dumping data for table `customerorder`
--

INSERT INTO `customerorder` (`OrderID`, `OrderDate`, `Price`, `CustomerID`, `CardNumber`, `Status`) VALUES
(1, '2026-12-01', 550.00, 1, 'TEST-CARD-001', 'Confirmed'),
(2, '2026-12-03', 400.00, 2, 'TEST-CARD-002', 'Pending'),
(3, '2026-12-05', 350.00, 3, 'TEST-CARD-003', 'Confirmed');

--
-- Triggers `customerorder`
--
DELIMITER $$
CREATE TRIGGER `addCustomerOrderAutomatic` BEFORE INSERT ON `customerorder` FOR EACH ROW BEGIN
    INSERT INTO `Order` (OrderDate, Price, OrderType)
    VALUES (NEW.OrderDate, NEW.Price, 'Customer');
    SET NEW.OrderID = LAST_INSERT_ID();
END
$$
DELIMITER ;

-- --------------------------------------------------------

--
-- Table structure for table `customerphone`
--

CREATE TABLE `customerphone` (
  `CustomerID` int(11) NOT NULL,
  `PhoneNumber` varchar(20) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `customerphone`
--

INSERT INTO `customerphone` (`CustomerID`, `PhoneNumber`) VALUES
(1, '01011111111'),
(1, '01111111111'),
(2, '01022222222'),
(3, '01033333333'),
(4, '01044444444'),
(5, '01055555555');

-- --------------------------------------------------------

--
-- Table structure for table `order`
--

CREATE TABLE `order` (
  `OrderID` int(11) NOT NULL,
  `OrderDate` date NOT NULL,
  `Price` decimal(10,2) NOT NULL,
  `OrderType` varchar(20) NOT NULL
) ;

--
-- Dumping data for table `order`
--

INSERT INTO `order` (`OrderID`, `OrderDate`, `Price`, `OrderType`) VALUES
(1, '2026-12-01', 550.00, 'Customer'),
(2, '2026-12-03', 400.00, 'Customer'),
(3, '2026-12-05', 350.00, 'Customer'),
(4, '2026-12-10', 2000.00, 'Publisher'),
(5, '2026-12-12', 1500.00, 'Publisher');

-- --------------------------------------------------------

--
-- Table structure for table `orderitem`
--

CREATE TABLE `orderitem` (
  `OrderID` int(11) NOT NULL,
  `ISBN` varchar(20) NOT NULL,
  `Quantity` int(11) NOT NULL
) ;

--
-- Dumping data for table `orderitem`
--

INSERT INTO `orderitem` (`OrderID`, `ISBN`, `Quantity`) VALUES
(1, '978001', 1),
(1, '978002', 1),
(2, '978003', 1),
(2, '978006', 1),
(3, '978007', 1),
(4, '978001', 5),
(4, '978002', 3),
(5, '978003', 4),
(5, '978004', 2);

-- --------------------------------------------------------

--
-- Table structure for table `publisher`
--

CREATE TABLE `publisher` (
  `PublisherID` int(11) NOT NULL,
  `Name` varchar(100) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `publisher`
--

INSERT INTO `publisher` (`PublisherID`, `Name`) VALUES
(1, 'Knowledge House'),
(2, 'Future Publishing'),
(3, 'Academic Press'),
(4, 'Modern Books');

-- --------------------------------------------------------

--
-- Table structure for table `publisheraddress`
--

CREATE TABLE `publisheraddress` (
  `PublisherID` int(11) NOT NULL,
  `Address` varchar(255) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `publisheraddress`
--

INSERT INTO `publisheraddress` (`PublisherID`, `Address`) VALUES
(1, 'Alexandria, Egypt'),
(1, 'Cairo, Egypt'),
(2, 'Giza, Egypt'),
(3, 'Cairo, Egypt'),
(4, 'Mansoura, Egypt');

-- --------------------------------------------------------

--
-- Table structure for table `publisherorder`
--

CREATE TABLE `publisherorder` (
  `OrderID` int(11) NOT NULL,
  `OrderDate` date NOT NULL,
  `Price` decimal(10,2) NOT NULL,
  `PublisherID` int(11) NOT NULL,
  `Status` varchar(20) NOT NULL
) ;

--
-- Dumping data for table `publisherorder`
--

INSERT INTO `publisherorder` (`OrderID`, `OrderDate`, `Price`, `PublisherID`, `Status`) VALUES
(4, '2026-12-10', 2000.00, 1, 'Pending'),
(5, '2026-12-12', 1500.00, 2, 'Confirmed');

--
-- Triggers `publisherorder`
--
DELIMITER $$
CREATE TRIGGER `addPublisherOrderAutomatic` BEFORE INSERT ON `publisherorder` FOR EACH ROW BEGIN
    INSERT INTO `Order` (OrderDate, Price, OrderType)
    VALUES (NEW.OrderDate, NEW.Price, 'Publisher');
    SET NEW.OrderID = LAST_INSERT_ID();
END
$$
DELIMITER ;
DELIMITER $$
CREATE TRIGGER `updateStockAfterConfirmation` AFTER UPDATE ON `publisherorder` FOR EACH ROW BEGIN
    IF OLD.`Status` = 'Pending'
       AND NEW.`Status` = 'Confirmed' THEN
        UPDATE Book
        JOIN OrderItem ON Book.ISBN = OrderItem.ISBN
        SET Book.Stock = Book.Stock + OrderItem.Quantity
        WHERE OrderItem.OrderID = NEW.OrderID;
    END IF;
END
$$
DELIMITER ;

-- --------------------------------------------------------

--
-- Table structure for table `publisherphone`
--

CREATE TABLE `publisherphone` (
  `PublisherID` int(11) NOT NULL,
  `PhoneNumber` varchar(20) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `publisherphone`
--

INSERT INTO `publisherphone` (`PublisherID`, `PhoneNumber`) VALUES
(1, '034444444'),
(1, '034555555'),
(2, '023333333'),
(3, '022222222'),
(4, '050111111');

-- --------------------------------------------------------

--
-- Table structure for table `shoppingcart`
--

CREATE TABLE `shoppingcart` (
  `CartID` int(11) NOT NULL,
  `NoOfItems` int(11) DEFAULT NULL,
  `CustomerID` int(11) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `shoppingcart`
--

INSERT INTO `shoppingcart` (`CartID`, `NoOfItems`, `CustomerID`) VALUES
(1, 2, 1),
(2, 2, 2),
(3, 1, 3),
(4, 2, 4),
(5, 1, 5);

-- --------------------------------------------------------

--
-- Table structure for table `user`
--

CREATE TABLE `user` (
  `UserID` int(11) NOT NULL,
  `Username` varchar(50) DEFAULT NULL,
  `Email` varchar(100) DEFAULT NULL,
  `PasswordHash` varchar(255) DEFAULT NULL,
  `FName` varchar(50) DEFAULT NULL,
  `LName` varchar(50) DEFAULT NULL,
  `Role` varchar(30) DEFAULT NULL
) ;

--
-- Dumping data for table `user`
--

INSERT INTO `user` (`UserID`, `Username`, `Email`, `PasswordHash`, `FName`, `LName`, `Role`) VALUES
(1, 'ahmed123', 'ahmed@gmail.com', 'hash001', 'Ahmed', 'Ali', 'Customer'),
(2, 'sara456', 'sara@gmail.com', 'hash002', 'Sara', 'Mohamed', 'Customer'),
(3, 'omar789', 'omar@gmail.com', 'hash003', 'Omar', 'Hassan', 'Customer'),
(4, 'nour321', 'nour@gmail.com', 'hash004', 'Nour', 'Ahmed', 'Customer'),
(5, 'mariam654', 'mariam@gmail.com', 'hash005', 'Mariam', 'Khaled', 'Customer'),
(6, 'admin01', 'admin@gmail.com', 'hash006', 'Store', 'Admin', 'Admin');

--
-- Triggers `user`
--
DELIMITER $$
CREATE TRIGGER `addCustomerAutomatic` AFTER INSERT ON `user` FOR EACH ROW INSERT INTO Customer(UserID)
SELECT NEW.UserID
WHERE NEW.Role ='Customer'
$$
DELIMITER ;

-- --------------------------------------------------------

--
-- Table structure for table `writes_book`
--

CREATE TABLE `writes_book` (
  `ISBN` varchar(20) NOT NULL,
  `AuthorID` int(11) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `writes_book`
--

INSERT INTO `writes_book` (`ISBN`, `AuthorID`) VALUES
('978001', 1),
('978002', 2),
('978003', 3),
('978004', 4),
('978005', 5),
('978006', 6),
('978007', 1),
('978007', 2),
('978008', 3);

--
-- Indexes for dumped tables
--

--
-- Indexes for table `author`
--
ALTER TABLE `author`
  ADD PRIMARY KEY (`AuthorID`);

--
-- Indexes for table `book`
--
ALTER TABLE `book`
  ADD PRIMARY KEY (`ISBN`),
  ADD KEY `PublisherID` (`PublisherID`);

--
-- Indexes for table `cartitem`
--
ALTER TABLE `cartitem`
  ADD PRIMARY KEY (`CartID`,`ISBN`),
  ADD KEY `ISBN` (`ISBN`);

--
-- Indexes for table `creditcard`
--
ALTER TABLE `creditcard`
  ADD PRIMARY KEY (`CardNumber`),
  ADD KEY `CustomerID` (`CustomerID`);

--
-- Indexes for table `customer`
--
ALTER TABLE `customer`
  ADD PRIMARY KEY (`UserID`);

--
-- Indexes for table `customerorder`
--
ALTER TABLE `customerorder`
  ADD PRIMARY KEY (`OrderID`),
  ADD KEY `CustomerID` (`CustomerID`),
  ADD KEY `CardNumber` (`CardNumber`);

--
-- Indexes for table `customerphone`
--
ALTER TABLE `customerphone`
  ADD PRIMARY KEY (`CustomerID`,`PhoneNumber`);

--
-- Indexes for table `order`
--
ALTER TABLE `order`
  ADD PRIMARY KEY (`OrderID`);

--
-- Indexes for table `orderitem`
--
ALTER TABLE `orderitem`
  ADD PRIMARY KEY (`OrderID`,`ISBN`),
  ADD KEY `ISBN` (`ISBN`);

--
-- Indexes for table `publisher`
--
ALTER TABLE `publisher`
  ADD PRIMARY KEY (`PublisherID`);

--
-- Indexes for table `publisheraddress`
--
ALTER TABLE `publisheraddress`
  ADD PRIMARY KEY (`PublisherID`,`Address`);

--
-- Indexes for table `publisherorder`
--
ALTER TABLE `publisherorder`
  ADD PRIMARY KEY (`OrderID`),
  ADD KEY `PublisherID` (`PublisherID`);

--
-- Indexes for table `publisherphone`
--
ALTER TABLE `publisherphone`
  ADD PRIMARY KEY (`PublisherID`,`PhoneNumber`);

--
-- Indexes for table `shoppingcart`
--
ALTER TABLE `shoppingcart`
  ADD PRIMARY KEY (`CartID`),
  ADD UNIQUE KEY `CustomerID` (`CustomerID`);

--
-- Indexes for table `user`
--
ALTER TABLE `user`
  ADD PRIMARY KEY (`UserID`),
  ADD UNIQUE KEY `Username` (`Username`),
  ADD UNIQUE KEY `Email` (`Email`);

--
-- Indexes for table `writes_book`
--
ALTER TABLE `writes_book`
  ADD PRIMARY KEY (`ISBN`,`AuthorID`),
  ADD KEY `AuthorID` (`AuthorID`);

--
-- AUTO_INCREMENT for dumped tables
--

--
-- AUTO_INCREMENT for table `author`
--
ALTER TABLE `author`
  MODIFY `AuthorID` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=7;

--
-- AUTO_INCREMENT for table `order`
--
ALTER TABLE `order`
  MODIFY `OrderID` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT for table `publisher`
--
ALTER TABLE `publisher`
  MODIFY `PublisherID` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=5;

--
-- AUTO_INCREMENT for table `shoppingcart`
--
ALTER TABLE `shoppingcart`
  MODIFY `CartID` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=6;

--
-- AUTO_INCREMENT for table `user`
--
ALTER TABLE `user`
  MODIFY `UserID` int(11) NOT NULL AUTO_INCREMENT;

--
-- Constraints for dumped tables
--

--
-- Constraints for table `book`
--
ALTER TABLE `book`
  ADD CONSTRAINT `book_ibfk_1` FOREIGN KEY (`PublisherID`) REFERENCES `publisher` (`PublisherID`) ON UPDATE CASCADE;

--
-- Constraints for table `cartitem`
--
ALTER TABLE `cartitem`
  ADD CONSTRAINT `cartitem_ibfk_1` FOREIGN KEY (`CartID`) REFERENCES `shoppingcart` (`CartID`) ON DELETE CASCADE ON UPDATE CASCADE,
  ADD CONSTRAINT `cartitem_ibfk_2` FOREIGN KEY (`ISBN`) REFERENCES `book` (`ISBN`) ON DELETE CASCADE ON UPDATE CASCADE;

--
-- Constraints for table `creditcard`
--
ALTER TABLE `creditcard`
  ADD CONSTRAINT `creditcard_ibfk_1` FOREIGN KEY (`CustomerID`) REFERENCES `customer` (`UserID`) ON DELETE CASCADE ON UPDATE CASCADE;

--
-- Constraints for table `customer`
--
ALTER TABLE `customer`
  ADD CONSTRAINT `customer_ibfk_1` FOREIGN KEY (`UserID`) REFERENCES `user` (`UserID`) ON DELETE CASCADE ON UPDATE CASCADE;

--
-- Constraints for table `customerorder`
--
ALTER TABLE `customerorder`
  ADD CONSTRAINT `customerorder_ibfk_1` FOREIGN KEY (`OrderID`) REFERENCES `order` (`OrderID`) ON DELETE CASCADE ON UPDATE CASCADE,
  ADD CONSTRAINT `customerorder_ibfk_2` FOREIGN KEY (`CustomerID`) REFERENCES `customer` (`UserID`) ON UPDATE CASCADE,
  ADD CONSTRAINT `customerorder_ibfk_3` FOREIGN KEY (`CardNumber`) REFERENCES `creditcard` (`CardNumber`) ON UPDATE CASCADE;

--
-- Constraints for table `customerphone`
--
ALTER TABLE `customerphone`
  ADD CONSTRAINT `customerphone_ibfk_1` FOREIGN KEY (`CustomerID`) REFERENCES `customer` (`UserID`) ON DELETE CASCADE ON UPDATE CASCADE;

--
-- Constraints for table `orderitem`
--
ALTER TABLE `orderitem`
  ADD CONSTRAINT `orderitem_ibfk_1` FOREIGN KEY (`OrderID`) REFERENCES `order` (`OrderID`) ON DELETE CASCADE ON UPDATE CASCADE,
  ADD CONSTRAINT `orderitem_ibfk_2` FOREIGN KEY (`ISBN`) REFERENCES `book` (`ISBN`) ON UPDATE CASCADE;

--
-- Constraints for table `publisheraddress`
--
ALTER TABLE `publisheraddress`
  ADD CONSTRAINT `publisheraddress_ibfk_1` FOREIGN KEY (`PublisherID`) REFERENCES `publisher` (`PublisherID`) ON DELETE CASCADE ON UPDATE CASCADE;

--
-- Constraints for table `publisherorder`
--
ALTER TABLE `publisherorder`
  ADD CONSTRAINT `publisherorder_ibfk_1` FOREIGN KEY (`OrderID`) REFERENCES `order` (`OrderID`) ON DELETE CASCADE ON UPDATE CASCADE,
  ADD CONSTRAINT `publisherorder_ibfk_2` FOREIGN KEY (`PublisherID`) REFERENCES `publisher` (`PublisherID`) ON UPDATE CASCADE;

--
-- Constraints for table `publisherphone`
--
ALTER TABLE `publisherphone`
  ADD CONSTRAINT `publisherphone_ibfk_1` FOREIGN KEY (`PublisherID`) REFERENCES `publisher` (`PublisherID`) ON DELETE CASCADE ON UPDATE CASCADE;

--
-- Constraints for table `shoppingcart`
--
ALTER TABLE `shoppingcart`
  ADD CONSTRAINT `shoppingcart_ibfk_1` FOREIGN KEY (`CustomerID`) REFERENCES `customer` (`UserID`) ON DELETE CASCADE ON UPDATE CASCADE;

--
-- Constraints for table `writes_book`
--
ALTER TABLE `writes_book`
  ADD CONSTRAINT `writes_book_ibfk_1` FOREIGN KEY (`ISBN`) REFERENCES `book` (`ISBN`) ON DELETE CASCADE ON UPDATE CASCADE,
  ADD CONSTRAINT `writes_book_ibfk_2` FOREIGN KEY (`AuthorID`) REFERENCES `author` (`AuthorID`) ON DELETE CASCADE ON UPDATE CASCADE;
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
