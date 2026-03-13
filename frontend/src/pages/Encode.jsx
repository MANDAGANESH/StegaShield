import { useState, useEffect } from "react"
import { useUser } from "@clerk/clerk-react"
import { getFriends } from "../hooks/friendsApi"
import { encodeMessage } from "../hooks/encodeApi"
import { toast } from "react-toastify"
import getPrivateKeys from "../utils/getPrivateKey"

export default function Encode(){

const {user} = useUser()

const [message,setMessage] = useState("")
const [coverText,setCoverText] = useState("")
const [friends,setFriends] = useState([])
const [selectedFriend,setSelectedFriend] = useState("")
const [stegoText,setStegoText] = useState("")
const [loading,setLoading] = useState(false)

const myEmail = user?.primaryEmailAddress?.emailAddress


useEffect(()=>{

 if(!myEmail) return

 getFriends(myEmail).then(data=>{

  const list = data.map(f=>{
   return f.senderEmail === myEmail
   ? f.receiverEmail
   : f.senderEmail
  })

  setFriends(list)

 })

},[myEmail])


const handleEmbed = async ()=>{

 if(!message || !selectedFriend || !coverText){

  toast.error("Fill all fields")
  return

 }

 setLoading(true)

 try{

 const keys = await getPrivateKeys(myEmail)

 const sk = keys.dilithiumPrivateKey

 const result = await encodeMessage({

  senderEmail: myEmail,
  receiverEmail: selectedFriend,
  message,
  coverText,
  secretKey: sk

 })

 setStegoText(result.stegoText)

 toast.success("Message embedded successfully")

 }catch(err){

 toast.error("Embedding failed")

 }

 setLoading(false)

}


return(

<div className="max-w-4xl mx-auto text-white mt-10">

<h2 className="text-3xl font-bold mb-6">
Encode Secret Message
</h2>


<textarea
className="w-full text-black p-3 rounded mb-4"
rows="4"
placeholder="Enter Secret Message"
value={message}
onChange={(e)=>setMessage(e.target.value)}
/>


<textarea
className="w-full text-black p-3 rounded mb-4"
rows="5"
placeholder="Enter Cover Text (Natural looking text)"
value={coverText}
onChange={(e)=>setCoverText(e.target.value)}
/>


<select
className="w-full text-black p-2 rounded mb-4"
value={selectedFriend}
onChange={(e)=>setSelectedFriend(e.target.value)}
>

<option value="">Select Friend</option>

{friends.map(f=>(
<option key={f} value={f}>{f}</option>
))}

</select>


<button
onClick={handleEmbed}
disabled={loading}
className={`px-6 py-3 rounded mt-4 ${
loading
? "bg-gray-600"
: "bg-green-600 hover:bg-green-700"
}`}
>

{loading ? "Embedding..." : "Embed Message"}

</button>


{stegoText && (

<div className="mt-8 bg-gray-800 p-4 rounded">

<h3 className="text-lg mb-2">
Generated Stego Text
</h3>

<p className="text-green-400 whitespace-pre-wrap">
{stegoText}
</p>

</div>

)}

</div>

)

}